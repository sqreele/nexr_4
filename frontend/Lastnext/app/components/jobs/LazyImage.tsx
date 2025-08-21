'use client';
import Image from 'next/image';
import React, { useMemo, useState } from 'react';

interface LazyImageProps {
	src: string | null | undefined;
	alt: string;
	className?: string;
	onError?: () => void;
}

export const LazyImage: React.FC<LazyImageProps> = ({ src, alt, className, onError }) => {
	const [useNativeImg, setUseNativeImg] = useState(false);
	
	const safeSrc = useMemo(() => {
		if (!src || typeof src !== 'string' || src.length === 0) return '';
		
		// If it's already a full URL, return as is
		if (src.startsWith('http://') || src.startsWith('https://')) {
			return src;
		}
		
		// If it's already a relative URL starting with /media/, return as is
		if (src.startsWith('/media/')) {
			return src;
		}
		
		// If it's a relative path, construct relative URL
		if (src.startsWith('maintenance_job_images/') || src.startsWith('profile_images/')) {
			return `/media/${src}`;
		}
		
		// For any other path, construct relative URL
		return `/media/${src}`;
	}, [src]);
	
	const isExternalUrl = safeSrc.startsWith('http://') || safeSrc.startsWith('https://');
	const shouldUnoptimize = isExternalUrl || safeSrc.includes('pcms.live');

	console.log('🎨 LazyImage Debug:', {
		originalSrc: src,
		safeSrc,
		isExternalUrl,
		shouldUnoptimize,
		useNativeImg,
		alt
	});

	if (useNativeImg || !safeSrc) {
		return (
			<img
				src={safeSrc}
				alt={alt}
				className={className}
				loading="lazy"
				onError={() => {
					console.error(`Failed to load image with native img: ${safeSrc}`);
					onError?.();
				}}
			/>
		);
	}

	return (
		<Image
			src={safeSrc}
			alt={alt}
			className={className}
			width={0}
			height={0}
			sizes="100vw"
			style={{ width: '100%', height: 'auto' }}
			loading="lazy"
			unoptimized={shouldUnoptimize}
			onError={() => {
				console.error(`Failed to load image with Next Image: ${safeSrc}`);
				// Fallback to native img tag if Next Image fails
				setUseNativeImg(true);
				onError?.();
			}}
		/>
	);
};

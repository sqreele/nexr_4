'use client';
import Image from 'next/image';
import React, { useMemo } from 'react';

interface LazyImageProps {
	src: string | null | undefined;
	alt: string;
	className?: string;
	onError?: () => void;
}

export const LazyImage: React.FC<LazyImageProps> = ({ src, alt, className, onError }) => {
	const safeSrc = useMemo(() => (typeof src === 'string' && src.length > 0 ? src : ''), [src]);
	const shouldBypassOptimization = useMemo(() => {
		if (!safeSrc) return true;
		const s = safeSrc.toLowerCase();
		return (
			s.startsWith('/media/') ||
			s.startsWith('https://pcms.live/media/') ||
			s.startsWith('http://pcms.live/media/') ||
			s.startsWith('https://www.pcms.live/media/') ||
			s.startsWith('http://www.pcms.live/media/')
		);
	}, [safeSrc]);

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
			unoptimized={shouldBypassOptimization}
			onError={() => {
				console.error(`Failed to load image: ${safeSrc}`);
				onError?.();
			}}
		/>
	);
};
